import { Component, useState } from 'react'
import { HStack, VStack, Textarea} from '@chakra-ui/react'
import { FaChalkboardTeacher } from 'react-icons/fa';
import { SiGoogleforms } from 'react-icons/si';
import { MyButton } from './components/Button';
import { Navbar } from './components/Navbar';
import './App.css'

function App() {
  return (
      <>
        <div>
          <Navbar />
            <HStack>
                <MyButton colorPalette='teal' variant='solid'>
                    <FaChalkboardTeacher /> For Supervisor
                </MyButton>
                <MyButton colorPalette='teal' variant='outline'>
                    <SiGoogleforms /> For Student
                </MyButton>
            </HStack>
            <Textarea variant="outline" placeholder="placeholder" />
        </div>
      </>
  )
}

export default App
